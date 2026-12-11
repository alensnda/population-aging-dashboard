package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 年龄组维表（22 组，0岁 至 100岁及以上）
 */
@Data
@TableName("dim_age_group")
public class DimAgeGroup {

    /** 年龄组编码（如 60-64、100+） */
    @TableId(type = IdType.INPUT)
    private String ageCode;

    /** 年龄组标签 */
    private String ageLabel;

    /** 下界（含）—— 排序用 */
    private Integer ageLower;

    /** 上界（含） */
    private Integer ageUpper;
}