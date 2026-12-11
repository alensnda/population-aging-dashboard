package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 省级行政区维表（31 省，adcode=0 表示全国）
 */
@Data
@TableName("dim_region")
public class DimRegion {

    /** 省级行政区划代码（如 110000） */
    @TableId(type = IdType.INPUT)
    private Long adcode;

    /** 简称（如 北京） */
    private String shortName;

    /** 全称（如 北京市） */
    private String fullName;
}